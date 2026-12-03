public class C15 {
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
        String preparar(Conteudo conteudo, boolean moldura, boolean selo) {
            if (conteudo == null) {
                throw new IllegalArgumentException("Conteúdo ausente");
            }
            String saida = conteudo.ler();
            if (moldura && selo) {
                saida = "<" + saida + ">";
                saida = saida + "!";
            } else if (moldura) {
                saida = "<" + saida + ">";
            } else if (selo) {
                saida = saida + "!";
            }
            return saida;
        }

        boolean vazio(Conteudo conteudo, boolean primeira, boolean segunda) {
            return preparar(conteudo, primeira, segunda).isEmpty();
        }

        int tamanho(Conteudo conteudo, boolean moldura, boolean selo) {
            return preparar(conteudo, moldura, selo).length();
        }
    }

    public static void main(String[] args) {
        Conteudo conteudo = new Texto("mensagem");
        Servico servico = new Servico();
        System.out.println(servico.preparar(conteudo, false, false));
        System.out.println(servico.preparar(conteudo, true, false));
        System.out.println(servico.preparar(conteudo, false, true));
        System.out.println(servico.preparar(conteudo, true, true));
        System.out.println(servico.tamanho(conteudo, true, true));
        System.out.println(servico.vazio(conteudo, false, false));
    }
}
