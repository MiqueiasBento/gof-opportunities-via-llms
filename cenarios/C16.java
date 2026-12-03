public class C16 {
    interface Conteudo {
        String ler();
    }

    static final class Texto implements Conteudo {
        private final String base;
        Texto(String base) {
            if (base == null) throw new IllegalArgumentException("Texto ausente");
            this.base = base;
        }
        public String ler() { return base; }
    }

    static final class Servico {
        String preparar(Conteudo conteudo, boolean cabecalho, boolean rodape) {
            if (conteudo == null) {
                throw new IllegalArgumentException("Conteúdo ausente");
            }
            String saida = conteudo.ler();
            if (cabecalho && rodape) {
                saida = "<" + saida + ">";
                saida = saida + "!";
            } else if (cabecalho) {
                saida = "<" + saida + ">";
            } else if (rodape) {
                saida = saida + "!";
            }
            return saida;
        }

        boolean vazio(Conteudo conteudo, boolean primeira, boolean segunda) {
            return preparar(conteudo, primeira, segunda).isEmpty();
        }

        int tamanho(Conteudo conteudo, boolean cabecalho, boolean rodape) {
            return preparar(conteudo, cabecalho, rodape).length();
        }
    }

    public static void main(String[] args) {
        Conteudo conteudo = new Texto("documento");
        Servico servico = new Servico();
        System.out.println(servico.preparar(conteudo, false, false));
        System.out.println(servico.preparar(conteudo, true, false));
        System.out.println(servico.preparar(conteudo, false, true));
        System.out.println(servico.preparar(conteudo, true, true));
        System.out.println(servico.tamanho(conteudo, true, true));
        System.out.println(servico.vazio(conteudo, false, false));
    }
}
